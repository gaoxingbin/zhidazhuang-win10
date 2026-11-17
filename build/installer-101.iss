#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-101 installer
#endif
#define AppVersion "101.0"
[Setup]
AppId={{81858101-0101-4101-8101-202611170101
AppName=只打庄81858-101
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-101
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-101
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer101
OutputBaseFilename=ZhiDaZhuang81858-B-101-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-101.exe
[Files]
Source: "{#BuildRoot}\dist101\ZhiDaZhuang81858-B-101\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-101"; Filename: "{app}\ZhiDaZhuang81858-B-101.exe"
Name: "{autoprograms}\只打庄81858-101"; Filename: "{app}\ZhiDaZhuang81858-B-101.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-101.exe"; Description: "启动只打庄81858-101"; Flags: postinstall nowait skipifsilent
