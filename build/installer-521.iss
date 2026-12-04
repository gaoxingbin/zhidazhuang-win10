#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-521 installer
#endif
#define AppVersion "521.0"
[Setup]
AppId={{81858521-0521-4521-8521-202620080521
AppName=只打庄81858-521
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-521
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-521
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer521
OutputBaseFilename=ZhiDaZhuang81858-521-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-521.exe
[Files]
Source: "{#BuildRoot}\dist521\ZhiDaZhuang81858-521\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-521"; Filename: "{app}\ZhiDaZhuang81858-521.exe"
Name: "{autoprograms}\只打庄81858-521"; Filename: "{app}\ZhiDaZhuang81858-521.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-521.exe"; Description: "启动只打庄81858-521"; Flags: postinstall nowait skipifsilent
