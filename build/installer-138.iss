#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-138 installer
#endif
#define AppVersion "138.0"
[Setup]
AppId={{81858138-0138-4138-8138-202613880138
AppName=只打庄81858-138
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-138
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-138
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer138
OutputBaseFilename=ZhiDaZhuang81858-B-138-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-138.exe
[Files]
Source: "{#BuildRoot}\dist138\ZhiDaZhuang81858-B-138\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-138"; Filename: "{app}\ZhiDaZhuang81858-B-138.exe"
Name: "{autoprograms}\只打庄81858-138"; Filename: "{app}\ZhiDaZhuang81858-B-138.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-138.exe"; Description: "启动只打庄81858-138"; Flags: postinstall nowait skipifsilent
