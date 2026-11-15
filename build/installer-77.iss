#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-77 installer
#endif
#define AppVersion "77.0"
[Setup]
AppId={{81858077-7777-4077-8077-202611150077}
AppName=只打庄81858-77
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-77
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-77
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer77
OutputBaseFilename=ZhiDaZhuang81858-B-77-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-77.exe
[Files]
Source: "{#BuildRoot}\dist77\ZhiDaZhuang81858-B-77\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-77"; Filename: "{app}\ZhiDaZhuang81858-B-77.exe"
Name: "{autoprograms}\只打庄81858-77"; Filename: "{app}\ZhiDaZhuang81858-B-77.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-77.exe"; Description: "启动只打庄81858-77"; Flags: postinstall nowait skipifsilent
