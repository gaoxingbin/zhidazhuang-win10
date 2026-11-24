#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-144 installer
#endif
#define AppVersion "144.0"
[Setup]
AppId={{81858144-0144-4144-8144-202614480144
AppName=只打庄81858-144
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-144
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-144
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer144
OutputBaseFilename=ZhiDaZhuang81858-B-144-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-144.exe
[Files]
Source: "{#BuildRoot}\dist144\ZhiDaZhuang81858-B-144\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-144"; Filename: "{app}\ZhiDaZhuang81858-B-144.exe"
Name: "{autoprograms}\只打庄81858-144"; Filename: "{app}\ZhiDaZhuang81858-B-144.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-144.exe"; Description: "启动只打庄81858-144"; Flags: postinstall nowait skipifsilent
