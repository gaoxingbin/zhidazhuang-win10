#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-216 installer
#endif
#define AppVersion "216.0"
[Setup]
AppId={{81858216-0216-4216-8216-202620080216
AppName=只打庄81858-216
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-216
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-216
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer216
OutputBaseFilename=ZhiDaZhuang81858-B-216-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-216.exe
[Files]
Source: "{#BuildRoot}\dist216\ZhiDaZhuang81858-B-216\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-216"; Filename: "{app}\ZhiDaZhuang81858-B-216.exe"
Name: "{autoprograms}\只打庄81858-216"; Filename: "{app}\ZhiDaZhuang81858-B-216.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-216.exe"; Description: "启动只打庄81858-216"; Flags: postinstall nowait skipifsilent
