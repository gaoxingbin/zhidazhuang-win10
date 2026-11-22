#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-133 installer
#endif
#define AppVersion "133.0"
[Setup]
AppId={{81858133-0133-4133-8133-202613380133
AppName=只打庄81858-133
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-133
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-133
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer133
OutputBaseFilename=ZhiDaZhuang81858-B-133-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-133.exe
[Files]
Source: "{#BuildRoot}\dist133\ZhiDaZhuang81858-B-133\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-133"; Filename: "{app}\ZhiDaZhuang81858-B-133.exe"
Name: "{autoprograms}\只打庄81858-133"; Filename: "{app}\ZhiDaZhuang81858-B-133.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-133.exe"; Description: "启动只打庄81858-133"; Flags: postinstall nowait skipifsilent
