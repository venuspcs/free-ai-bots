Unicode true
!include "MUI2.nsh"
!define APPNAME "Savings Finder"
!define VERSION "1.0.0"
Name "${APPNAME}"
OutFile "SavingsFinder-Setup-${VERSION}-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\Savings Finder"
RequestExecutionLevel user
SetCompressor /SOLID lzma
BrandingText "Savings Finder ${VERSION} - Veteran Prepper"
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "modern-wizard.bmp"
!define MUI_FINISHPAGE_RUN "$INSTDIR\python\pythonw.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "-m savfind"
!define MUI_FINISHPAGE_RUN_TEXT "Start Savings Finder"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
  SetOutPath "$INSTDIR"
  File /r "tree\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  SetOutPath "$INSTDIR\app"
  CreateShortcut "$SMPROGRAMS\Savings Finder.lnk" "$INSTDIR\python\pythonw.exe" "-m savfind" "$INSTDIR\icon.ico" 0
  CreateShortcut "$DESKTOP\Savings Finder.lnk" "$INSTDIR\python\pythonw.exe" "-m savfind" "$INSTDIR\icon.ico" 0
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder" "DisplayName" "Savings Finder"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder" "Publisher" "Veteran Prepper"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder" "DisplayIcon" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder" "UninstallString" "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\Savings Finder.lnk"
  Delete "$DESKTOP\Savings Finder.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\SavingsFinder"
  RMDir /r "$INSTDIR"
SectionEnd
