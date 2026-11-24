#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-150 installer
#endif
#define AppVersion "150.0"
[Setup]
AppId={{81858150-0150-4150-8150-202615080150
AppName=只打庄81858-150
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-150
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-150
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer150
OutputBaseFilename=ZhiDaZhuang81858-B-150-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-150.exe
[Files]
Source: "{#BuildRoot}\dist150\ZhiDaZhuang81858-B-150\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-150"; Filename: "{app}\ZhiDaZhuang81858-B-150.exe"
Name: "{autoprograms}\只打庄81858-150"; Filename: "{app}\ZhiDaZhuang81858-B-150.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-150.exe"; Description: "启动只打庄81858-150"; Flags: postinstall nowait skipifsilent
