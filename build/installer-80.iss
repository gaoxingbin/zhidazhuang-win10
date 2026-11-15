#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-80 installer
#endif
#define AppVersion "80.0"
[Setup]
AppId={{81858080-8080-4080-8080-202611150081
AppName=只打庄81858-80
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-80
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-80
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer80
OutputBaseFilename=ZhiDaZhuang81858-B-80-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-80.exe
[Files]
Source: "{#BuildRoot}\dist80\ZhiDaZhuang81858-B-80\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-80"; Filename: "{app}\ZhiDaZhuang81858-B-80.exe"
Name: "{autoprograms}\只打庄81858-80"; Filename: "{app}\ZhiDaZhuang81858-B-80.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-80.exe"; Description: "启动只打庄81858-80"; Flags: postinstall nowait skipifsilent
