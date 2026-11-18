#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-107 installer
#endif
#define AppVersion "107.0"
[Setup]
AppId={{81858107-0107-4107-8107-202611170107
AppName=只打庄81858-107
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-107
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-107
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer107
OutputBaseFilename=ZhiDaZhuang81858-B-107-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-107.exe
[Files]
Source: "{#BuildRoot}\dist107\ZhiDaZhuang81858-B-107\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-107"; Filename: "{app}\ZhiDaZhuang81858-B-107.exe"
Name: "{autoprograms}\只打庄81858-107"; Filename: "{app}\ZhiDaZhuang81858-B-107.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-107.exe"; Description: "启动只打庄81858-107"; Flags: postinstall nowait skipifsilent
