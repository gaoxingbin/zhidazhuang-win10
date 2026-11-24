#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-152 installer
#endif
#define AppVersion "152.0"
[Setup]
AppId={{81858152-0152-4152-8152-202615280152
AppName=只打庄81858-152
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-152
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-152
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer152
OutputBaseFilename=ZhiDaZhuang81858-B-152-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-152.exe
[Files]
Source: "{#BuildRoot}\dist152\ZhiDaZhuang81858-B-152\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-152"; Filename: "{app}\ZhiDaZhuang81858-B-152.exe"
Name: "{autoprograms}\只打庄81858-152"; Filename: "{app}\ZhiDaZhuang81858-B-152.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-152.exe"; Description: "启动只打庄81858-152"; Flags: postinstall nowait skipifsilent
