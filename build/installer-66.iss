#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-66 installer
#endif
#define AppVersion "66.0"
[Setup]
AppId={{81858066-6666-6666-8064-202611130066}
AppName=只打庄81858-66
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-66
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-66
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer66
OutputBaseFilename=ZhiDaZhuang81858-B-66-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-66.exe
[Files]
Source: "{#BuildRoot}\dist66\ZhiDaZhuang81858-B-66\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-66"; Filename: "{app}\ZhiDaZhuang81858-B-66.exe"
Name: "{autoprograms}\只打庄81858-66"; Filename: "{app}\ZhiDaZhuang81858-B-66.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-66.exe"; Description: "启动只打庄81858-66"; Flags: postinstall nowait skipifsilent
