#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-127 installer
#endif
#define AppVersion "127.0"
[Setup]
AppId={{81858127-0127-4127-8127-202612780127
AppName=只打庄81858-127
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-127
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-127
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer127
OutputBaseFilename=ZhiDaZhuang81858-B-127-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-127.exe
[Files]
Source: "{#BuildRoot}\dist127\ZhiDaZhuang81858-B-127\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-127"; Filename: "{app}\ZhiDaZhuang81858-B-127.exe"
Name: "{autoprograms}\只打庄81858-127"; Filename: "{app}\ZhiDaZhuang81858-B-127.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-127.exe"; Description: "启动只打庄81858-127"; Flags: postinstall nowait skipifsilent
