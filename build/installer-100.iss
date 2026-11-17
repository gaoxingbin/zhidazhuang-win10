#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-100 installer
#endif
#define AppVersion "100.0"
[Setup]
AppId={{81858100-0100-4100-8100-202611170100
AppName=只打庄81858-100
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-100
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-100
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer100
OutputBaseFilename=ZhiDaZhuang81858-B-100-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-100.exe
[Files]
Source: "{#BuildRoot}\dist100\ZhiDaZhuang81858-B-100\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-100"; Filename: "{app}\ZhiDaZhuang81858-B-100.exe"
Name: "{autoprograms}\只打庄81858-100"; Filename: "{app}\ZhiDaZhuang81858-B-100.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-100.exe"; Description: "启动只打庄81858-100"; Flags: postinstall nowait skipifsilent
