/* DKB-Setup.exe: thin GUI-subsystem entrypoint beside python\pythonw.exe.
 * Double-clicking opens pythonw.exe -m installer.gui. When started with
 * CLI/frontend options (--prepare, --source, --dest, --play, etc.), passes
 * standard handles through, waits for completion, and returns its exit code.
 */
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>

#define PATH_CHARS 32768
#define CMD_CHARS  32768

static int is_file(const wchar_t *path) {
    DWORD a = GetFileAttributesW(path);
    return a != INVALID_FILE_ATTRIBUTES && !(a & FILE_ATTRIBUTE_DIRECTORY);
}

static int frontend_run(const wchar_t *args) {
    static const wchar_t *const opts[] = {
        L"--dest", L"--source", L"--prepare", L"--nup", L"--exefs", L"--romfs",
        L"--keys", L"--update", L"--verify", L"--clean", L"--uninstall", L"--play"
    };
    for (size_t i = 0; i < sizeof opts / sizeof *opts; i++) {
        size_t n = wcslen(opts[i]);
        for (const wchar_t *p = wcsstr(args, opts[i]); p; p = wcsstr(p + 1, opts[i])) {
            if ((p == args || p[-1] == L' ' || p[-1] == L'"') &&
                (!p[n] || p[n] == L' ' || p[n] == L'=' || p[n] == L'"'))
                return 1;
        }
    }
    return 0;
}

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE prev, LPWSTR args, int show) {
    (void)inst, (void)prev, (void)show;
    wchar_t exe[PATH_CHARS], folder[PATH_CHARS], python[PATH_CHARS], cmd[CMD_CHARS];
    if (!args) args = L"";
    DWORD n = GetModuleFileNameW(NULL, exe, PATH_CHARS);
    if (n == 0 || n >= PATH_CHARS) return 1;
    wcscpy(folder, exe);
    wchar_t *slash = wcsrchr(folder, L'\\');
    if (slash) *slash = 0;

    int wait_child = frontend_run(args);
    if (swprintf(python, PATH_CHARS, L"%ls\\python\\pythonw.exe", folder) < 0 || !is_file(python)) {
        if (swprintf(python, PATH_CHARS, L"%ls\\python\\python.exe", folder) < 0 || !is_file(python)) {
            MessageBoxW(NULL, L"python\\pythonw.exe is missing beside DKB-Setup.exe.", L"DKB Setup", MB_OK | MB_ICONERROR);
            return 1;
        }
    }
    if (swprintf(cmd, CMD_CHARS, L"\"%ls\" -m installer.gui%ls%ls", python, args[0] ? L" " : L"", args) < 0)
        return 1;

    STARTUPINFOW si = {sizeof si};
    PROCESS_INFORMATION pi;
    if (wait_child) {
        si.dwFlags = STARTF_USESTDHANDLES;
        si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
        si.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
        si.hStdError = GetStdHandle(STD_ERROR_HANDLE);
    }
    if (!CreateProcessW(python, cmd, NULL, NULL, wait_child, CREATE_NO_WINDOW, NULL, folder, &si, &pi)) {
        MessageBoxW(NULL, L"Could not start python -m installer.gui.", L"DKB Setup", MB_OK | MB_ICONERROR);
        return 1;
    }
    CloseHandle(pi.hThread);
    DWORD code = 0;
    if (wait_child) {
        WaitForSingleObject(pi.hProcess, INFINITE);
        if (!GetExitCodeProcess(pi.hProcess, &code)) code = 1;
    }
    CloseHandle(pi.hProcess);
    return (int)code;
}
