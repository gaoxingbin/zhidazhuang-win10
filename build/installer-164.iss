#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-164 installer
#endif
#define AppVersion "164.0"
[Setup]
AppId={{81858164-0164-4164-8164-202616480164
AppName=只打庄81858-164
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-164
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-164
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer164
OutputBaseFilename=ZhiDaZhuang81858-B-164-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-164.exe
[Files]
Source: "{#BuildRoot}\dist164\ZhiDaZhuang81858-B-164\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-164"; Filename: "{app}\ZhiDaZhuang81858-B-164.exe"
Name: "{autoprograms}\只打庄81858-164"; Filename: "{app}\ZhiDaZhuang81858-B-164.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-164.exe"; Description: "启动只打庄81858-164"; Flags: postinstall nowait skipifsilent
