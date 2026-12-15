Unicode true
!include "MUI2.nsh"
!define APPNAME "News Aggregator"
!define VERSION "1.0.1"
Name "${APPNAME}"
OutFile "NewsAggregator-Setup-${VERSION}-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\News Aggregator"
RequestExecutionLevel user
SetCompressor /SOLID lzma
BrandingText "News Aggregator ${VERSION} - Veteran Prepper"
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "modern-wizard.bmp"
!define MUI_FINISHPAGE_RUN "$INSTDIR\python\pythonw.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "-m newsagg"
!define MUI_FINISHPAGE_RUN_TEXT "Start News Aggregator"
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
  CreateShortcut "$SMPROGRAMS\News Aggregator.lnk" "$INSTDIR\python\pythonw.exe" "-m newsagg" "$INSTDIR\icon.ico" 0
  CreateShortcut "$DESKTOP\News Aggregator.lnk" "$INSTDIR\python\pythonw.exe" "-m newsagg" "$INSTDIR\icon.ico" 0
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator" "DisplayName" "News Aggregator"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator" "Publisher" "Veteran Prepper"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator" "DisplayIcon" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator" "UninstallString" "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\News Aggregator.lnk"
  Delete "$DESKTOP\News Aggregator.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NewsAggregator"
  RMDir /r "$INSTDIR"
SectionEnd
