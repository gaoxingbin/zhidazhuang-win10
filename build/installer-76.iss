#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-76 installer
#endif
#define AppVersion "76.0"
[Setup]
AppId={{81858076-7676-4076-8076-202611150076}
AppName=只打庄81858-76
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-76
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-76
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer76
OutputBaseFilename=ZhiDaZhuang81858-B-76-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-76.exe
[Files]
Source: "{#BuildRoot}\dist76\ZhiDaZhuang81858-B-76\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-76"; Filename: "{app}\ZhiDaZhuang81858-B-76.exe"
Name: "{autoprograms}\只打庄81858-76"; Filename: "{app}\ZhiDaZhuang81858-B-76.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-76.exe"; Description: "启动只打庄81858-76"; Flags: postinstall nowait skipifsilent
