#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-136 installer
#endif
#define AppVersion "136.0"
[Setup]
AppId={{81858136-0136-4136-8136-202613680136
AppName=只打庄81858-136
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-136
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-136
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer136
OutputBaseFilename=ZhiDaZhuang81858-B-136-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-136.exe
[Files]
Source: "{#BuildRoot}\dist136\ZhiDaZhuang81858-B-136\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-136"; Filename: "{app}\ZhiDaZhuang81858-B-136.exe"
Name: "{autoprograms}\只打庄81858-136"; Filename: "{app}\ZhiDaZhuang81858-B-136.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-136.exe"; Description: "启动只打庄81858-136"; Flags: postinstall nowait skipifsilent
