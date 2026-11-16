#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-93 installer
#endif
#define AppVersion "93.0"
[Setup]
AppId={{81859393-9393-4093-9393-202611160093
AppName=只打庄81858-93
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-93
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-93
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer93
OutputBaseFilename=ZhiDaZhuang81858-B-93-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-93.exe
[Files]
Source: "{#BuildRoot}\dist93\ZhiDaZhuang81858-B-93\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-93"; Filename: "{app}\ZhiDaZhuang81858-B-93.exe"
Name: "{autoprograms}\只打庄81858-93"; Filename: "{app}\ZhiDaZhuang81858-B-93.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-93.exe"; Description: "启动只打庄81858-93"; Flags: postinstall nowait skipifsilent
