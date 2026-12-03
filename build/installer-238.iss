#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-238 installer
#endif
#define AppVersion "238.0"
[Setup]
AppId={{81858238-0238-4238-8238-202620080238
AppName=只打庄81858-238
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-238
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-238
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer238
OutputBaseFilename=ZhiDaZhuang81858-B-238-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-238.exe
[Files]
Source: "{#BuildRoot}\dist238\ZhiDaZhuang81858-B-238\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-238"; Filename: "{app}\ZhiDaZhuang81858-B-238.exe"
Name: "{autoprograms}\只打庄81858-238"; Filename: "{app}\ZhiDaZhuang81858-B-238.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-238.exe"; Description: "启动只打庄81858-238"; Flags: postinstall nowait skipifsilent
