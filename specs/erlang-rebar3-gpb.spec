%global realname rebar3_gpb_plugin

Name:		erlang-rebar3-gpb
Version:	3.0.2
Release:	%autorelease
Summary:	A protobuf compiler for Rebar3
License:	MIT
URL:		https://github.com/lrascao/%{realname}
VCS:		git:%{url}.git
Source:		%{url}/archive/%{version}/%{realname}-%{version}.tar.gz
BuildArch:	noarch
BuildRequires:	erlang-gpb
BuildSystem:	rebar3

%description
A Rebar3 plugin for automatically compiling .proto files using the gpb protobuf
compiler.

%files
%license LICENSE
%doc README.md
%{erlang_appdir}

%changelog
%autochangelog
