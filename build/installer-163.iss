#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-163 installer
#endif
#define AppVersion "163.0"
[Setup]
AppId={{81858163-0163-4163-8163-202616380163
AppName=只打庄81858-163
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-163
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-163
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer163
OutputBaseFilename=ZhiDaZhuang81858-B-163-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-163.exe
[Files]
Source: "{#BuildRoot}\dist163\ZhiDaZhuang81858-B-163\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-163"; Filename: "{app}\ZhiDaZhuang81858-B-163.exe"
Name: "{autoprograms}\只打庄81858-163"; Filename: "{app}\ZhiDaZhuang81858-B-163.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-163.exe"; Description: "启动只打庄81858-163"; Flags: postinstall nowait skipifsilent
