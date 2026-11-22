#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-125 installer
#endif
#define AppVersion "125.0"
[Setup]
AppId={{81858125-0125-4125-8125-202612580125
AppName=只打庄81858-125
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-125
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-125
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer125
OutputBaseFilename=ZhiDaZhuang81858-B-125-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-125.exe
[Files]
Source: "{#BuildRoot}\dist125\ZhiDaZhuang81858-B-125\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-125"; Filename: "{app}\ZhiDaZhuang81858-B-125.exe"
Name: "{autoprograms}\只打庄81858-125"; Filename: "{app}\ZhiDaZhuang81858-B-125.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-125.exe"; Description: "启动只打庄81858-125"; Flags: postinstall nowait skipifsilent
