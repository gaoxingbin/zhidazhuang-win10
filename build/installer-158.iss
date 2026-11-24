#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-158 installer
#endif
#define AppVersion "158.0"
[Setup]
AppId={{81858158-0158-4158-8158-202615880158
AppName=只打庄81858-158
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-158
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-158
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer158
OutputBaseFilename=ZhiDaZhuang81858-B-158-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-158.exe
[Files]
Source: "{#BuildRoot}\dist158\ZhiDaZhuang81858-B-158\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-158"; Filename: "{app}\ZhiDaZhuang81858-B-158.exe"
Name: "{autoprograms}\只打庄81858-158"; Filename: "{app}\ZhiDaZhuang81858-B-158.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-158.exe"; Description: "启动只打庄81858-158"; Flags: postinstall nowait skipifsilent
