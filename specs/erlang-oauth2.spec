%global srcname oauth2

Name:       erlang-%{srcname}
Version:    1.0.15
Release:    %autorelease
BuildArch:  noarch
License:    MIT
Summary:    An Erlang OAuth 2.0 implementation
URL:        https://github.com/kivra/%{srcname}
VCS:        git:%{url}.git
Source:     %{url}/archive/v%{version}/%{srcname}-%{version}.tar.gz
BuildRequires: erlang-meck
BuildRequires: erlang-proper
BuildSystem:   rebar3

%description
%{summary}.

%files
%license LICENSE
%doc README.md
%{erlang_appdir}/

%changelog
%autochangelog
