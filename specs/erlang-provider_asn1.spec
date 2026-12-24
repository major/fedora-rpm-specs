%global srcname provider_asn1

Name: erlang-%{srcname}
Version: 0.4.1
Release: %autorelease
BuildArch: noarch
License: MIT
Summary: Compile ASN.1 with Rebar3
URL: https://github.com/knusbaum/provider_asn1
VCS: git:%{url}.git
Source: %{url}/archive/%{version}/%{srcname}-%{version}.tar.gz
BuildSystem: rebar3

%description
%{summary}.

%files
%license LICENSE
%doc README.md
%{erlang_appdir}

%changelog
%autochangelog
