#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-81 installer
#endif
#define AppVersion "81.0"
[Setup]
AppId={{81858181-8181-4081-8181-202611150081
AppName=只打庄81858-81
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-81
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-81
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer81
OutputBaseFilename=ZhiDaZhuang81858-B-81-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-81.exe
[Files]
Source: "{#BuildRoot}\dist81\ZhiDaZhuang81858-B-81\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-81"; Filename: "{app}\ZhiDaZhuang81858-B-81.exe"
Name: "{autoprograms}\只打庄81858-81"; Filename: "{app}\ZhiDaZhuang81858-B-81.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-81.exe"; Description: "启动只打庄81858-81"; Flags: postinstall nowait skipifsilent
