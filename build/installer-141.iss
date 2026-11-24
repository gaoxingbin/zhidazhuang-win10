#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-141 installer
#endif
#define AppVersion "141.0"
[Setup]
AppId={{81858141-0141-4141-8141-202614180141
AppName=只打庄81858-141
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-141
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-141
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer141
OutputBaseFilename=ZhiDaZhuang81858-B-141-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-141.exe
[Files]
Source: "{#BuildRoot}\dist141\ZhiDaZhuang81858-B-141\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-141"; Filename: "{app}\ZhiDaZhuang81858-B-141.exe"
Name: "{autoprograms}\只打庄81858-141"; Filename: "{app}\ZhiDaZhuang81858-B-141.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-141.exe"; Description: "启动只打庄81858-141"; Flags: postinstall nowait skipifsilent
