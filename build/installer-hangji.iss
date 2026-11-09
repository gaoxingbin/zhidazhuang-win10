#ifndef BuildRoot
  #error BuildRoot is required for the isolated player hangji installer
#endif
#define AppVersion "1.0"
[Setup]
AppId={{81858160-6060-6060-8160-202611090160}
AppName=只打闲挂机打
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXianHangJiDa
UsePreviousAppDir=no
DefaultGroupName=只打闲挂机打
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer-hangji
OutputBaseFilename=ZhiDaXian-HangJiDa-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXianHangJiDa.exe
[Files]
Source: "{#BuildRoot}\dist-hangji\ZhiDaXianHangJiDa\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲挂机打"; Filename: "{app}\ZhiDaXianHangJiDa.exe"
Name: "{autoprograms}\只打闲挂机打"; Filename: "{app}\ZhiDaXianHangJiDa.exe"
[Run]
Filename: "{app}\ZhiDaXianHangJiDa.exe"; Description: "启动只打闲挂机打"; Flags: postinstall nowait skipifsilent
; Independent app ID, directory and data PROFILE protect the existing -59.
; No prior real-money data, backups or archived B/P history are included.
