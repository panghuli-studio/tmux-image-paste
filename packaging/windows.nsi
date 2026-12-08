Unicode true
Name "tmux Image Paste"
OutFile "@OUTPUT@"
InstallDir "$LOCALAPPDATA\Programs\tmux Image Paste"
RequestExecutionLevel user
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section
  SetOutPath "$INSTDIR"
  File /r "@SOURCE@\*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\tmux Image Paste.lnk" "$INSTDIR\tmux Image Paste.exe"
  CreateShortcut "$DESKTOP\tmux Image Paste.lnk" "$INSTDIR\tmux Image Paste.exe"
SectionEnd
Section "Uninstall"
  ExecWait '"$INSTDIR\tmux Image Paste.exe" --stop'
  Delete "$SMPROGRAMS\tmux Image Paste.lnk"
  Delete "$DESKTOP\tmux Image Paste.lnk"
  RMDir /r "$INSTDIR"
SectionEnd
