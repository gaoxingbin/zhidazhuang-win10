#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-176 installer
#endif
#define AppVersion "176.0"
[Setup]
AppId={{81858176-0176-4176-8176-202617680176
AppName=只打庄81858-176
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-176
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-176
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer176
OutputBaseFilename=ZhiDaZhuang81858-B-176-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-176.exe
[Files]
Source: "{#BuildRoot}\dist176\ZhiDaZhuang81858-B-176\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-176"; Filename: "{app}\ZhiDaZhuang81858-B-176.exe"
Name: "{autoprograms}\只打庄81858-176"; Filename: "{app}\ZhiDaZhuang81858-B-176.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-176.exe"; Description: "启动只打庄81858-176"; Flags: postinstall nowait skipifsilent
