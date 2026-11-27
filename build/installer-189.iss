#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-189 installer
#endif
#define AppVersion "189.0"
[Setup]
AppId={{81858189-0189-4189-8189-202618980189
AppName=只打庄81858-189
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-189
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-189
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer189
OutputBaseFilename=ZhiDaZhuang81858-B-189-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-189.exe
[Files]
Source: "{#BuildRoot}\dist189\ZhiDaZhuang81858-B-189\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-189"; Filename: "{app}\ZhiDaZhuang81858-B-189.exe"
Name: "{autoprograms}\只打庄81858-189"; Filename: "{app}\ZhiDaZhuang81858-B-189.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-189.exe"; Description: "启动只打庄81858-189"; Flags: postinstall nowait skipifsilent
