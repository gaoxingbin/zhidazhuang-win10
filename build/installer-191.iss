#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-191 installer
#endif
#define AppVersion "191.0"
[Setup]
AppId={{81858191-0191-4191-8191-202619180191
AppName=只打庄81858-191
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-191
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-191
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer191
OutputBaseFilename=ZhiDaZhuang81858-B-191-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-191.exe
[Files]
Source: "{#BuildRoot}\dist191\ZhiDaZhuang81858-B-191\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-191"; Filename: "{app}\ZhiDaZhuang81858-B-191.exe"
Name: "{autoprograms}\只打庄81858-191"; Filename: "{app}\ZhiDaZhuang81858-B-191.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-191.exe"; Description: "启动只打庄81858-191"; Flags: postinstall nowait skipifsilent
