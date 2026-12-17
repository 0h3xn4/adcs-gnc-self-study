; Hooks for the Windows installer (tauri.conf.json: bundle > windows > nsis >
; installerHooks).

; After an update the app's .exe has the same path as before, so Explorer
; can keep showing the old icon from its icon cache (Start menu, desktop
; shortcut, taskbar). SHCNE_ASSOCCHANGED (0x08000000) tells Explorer to drop
; its cached icons and draw them again from the new .exe.
!macro NSIS_HOOK_POSTINSTALL
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
!macroend
