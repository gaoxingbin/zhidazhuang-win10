#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-519 installer
#endif
#define AppVersion "519.0"
[Setup]
AppId={{81858519-0519-4519-8519-202620080519
AppName=只打庄81858-519
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-519
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-519
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer519
OutputBaseFilename=ZhiDaZhuang81858-519-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-519.exe
[Files]
Source: "{#BuildRoot}\dist519\ZhiDaZhuang81858-519\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-519"; Filename: "{app}\ZhiDaZhuang81858-519.exe"
Name: "{autoprograms}\只打庄81858-519"; Filename: "{app}\ZhiDaZhuang81858-519.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-519.exe"; Description: "启动只打庄81858-519"; Flags: postinstall nowait skipifsilent
