#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-155 installer
#endif
#define AppVersion "155.0"
[Setup]
AppId={{81858155-0155-4155-8155-202615580155
AppName=只打庄81858-155
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-155
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-155
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer155
OutputBaseFilename=ZhiDaZhuang81858-B-155-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-155.exe
[Files]
Source: "{#BuildRoot}\dist155\ZhiDaZhuang81858-B-155\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-155"; Filename: "{app}\ZhiDaZhuang81858-B-155.exe"
Name: "{autoprograms}\只打庄81858-155"; Filename: "{app}\ZhiDaZhuang81858-B-155.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-155.exe"; Description: "启动只打庄81858-155"; Flags: postinstall nowait skipifsilent
