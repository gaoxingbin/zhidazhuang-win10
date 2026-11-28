#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-198 installer
#endif
#define AppVersion "198.0"
[Setup]
AppId={{81858198-0198-4198-8198-202619880198
AppName=只打庄81858-198
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-198
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-198
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer198
OutputBaseFilename=ZhiDaZhuang81858-B-198-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-198.exe
[Files]
Source: "{#BuildRoot}\dist198\ZhiDaZhuang81858-B-198\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-198"; Filename: "{app}\ZhiDaZhuang81858-B-198.exe"
Name: "{autoprograms}\只打庄81858-198"; Filename: "{app}\ZhiDaZhuang81858-B-198.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-198.exe"; Description: "启动只打庄81858-198"; Flags: postinstall nowait skipifsilent
