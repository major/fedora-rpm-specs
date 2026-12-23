%global srcname fast_tls
%global p1_utils_ver 1.0.29

Name: erlang-%{srcname}
Version: 1.1.27
Release: %autorelease
License: Apache-2.0
Summary: TLS / SSL native driver for Erlang / Elixir
URL: https://github.com/processone/%{srcname}/
VCS: git:%{url}.git
Source: %{url}/archive/%{version}/%{srcname}-%{version}.tar.gz
# Set the default cipher list to PROFILE=SYSTEM.
# https://fedoraproject.org/wiki/Packaging:CryptoPolicies
Patch: erlang-fast_tls-0001-Use-the-system-ciphers-by-default.patch
Provides:  erlang-p1_tls = %{version}-%{release}
Obsoletes: erlang-p1_tls < 1.0.1
BuildRequires: gcc
BuildRequires: erlang-p1_utils >= %{p1_utils_ver}
BuildRequires: erlang-rebar3-pc
BuildRequires: openssl-devel
BuildSystem:   rebar3
Requires: erlang-p1_utils >= %{p1_utils_ver}

%description
TLS / SSL native driver for Erlang / Elixir. This is used by ejabberd.

%files
%license LICENSE.txt
%doc CHANGELOG.md
%doc README.md
%{erlang_appdir}

%changelog
%autochangelog
