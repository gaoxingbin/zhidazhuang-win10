#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-209 installer
#endif
#define AppVersion "209.0"
[Setup]
AppId={{81858209-0209-4209-8209-202620080209
AppName=只打庄81858-209
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-209
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-209
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer209
OutputBaseFilename=ZhiDaZhuang81858-B-209-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-209.exe
[Files]
Source: "{#BuildRoot}\dist209\ZhiDaZhuang81858-B-209\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-209"; Filename: "{app}\ZhiDaZhuang81858-B-209.exe"
Name: "{autoprograms}\只打庄81858-209"; Filename: "{app}\ZhiDaZhuang81858-B-209.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-209.exe"; Description: "启动只打庄81858-209"; Flags: postinstall nowait skipifsilent
