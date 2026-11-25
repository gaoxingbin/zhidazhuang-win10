#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-179 installer
#endif
#define AppVersion "179.0"
[Setup]
AppId={{81858179-0179-4179-8179-202617980179
AppName=只打庄81858-179
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-179
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-179
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer179
OutputBaseFilename=ZhiDaZhuang81858-B-179-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-179.exe
[Files]
Source: "{#BuildRoot}\dist179\ZhiDaZhuang81858-B-179\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-179"; Filename: "{app}\ZhiDaZhuang81858-B-179.exe"
Name: "{autoprograms}\只打庄81858-179"; Filename: "{app}\ZhiDaZhuang81858-B-179.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-179.exe"; Description: "启动只打庄81858-179"; Flags: postinstall nowait skipifsilent
