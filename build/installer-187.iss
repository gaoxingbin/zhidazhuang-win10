#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-187 installer
#endif
#define AppVersion "187.0"
[Setup]
AppId={{81858187-0187-4187-8187-202618780187
AppName=只打庄81858-187
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-187
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-187
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer187
OutputBaseFilename=ZhiDaZhuang81858-B-187-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-187.exe
[Files]
Source: "{#BuildRoot}\dist187\ZhiDaZhuang81858-B-187\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-187"; Filename: "{app}\ZhiDaZhuang81858-B-187.exe"
Name: "{autoprograms}\只打庄81858-187"; Filename: "{app}\ZhiDaZhuang81858-B-187.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-187.exe"; Description: "启动只打庄81858-187"; Flags: postinstall nowait skipifsilent
