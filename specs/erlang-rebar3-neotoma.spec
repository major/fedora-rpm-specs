%global realname rebar3_neotoma_plugin
%global git_commit 4a8cda5c959666c1a9ac8272203bf6a482608ee0
%global git_date 20151119

Name:		erlang-rebar3-neotoma
Version:	0
Release:	%autorelease -p -s %{git_date}git%{sub %git_commit 0 7}
BuildArch:	noarch
Summary:	A neotoma compiler for Rebar3
License:	Apache-2.0
URL:		https://github.com/tsloughter/%{realname}
VCS:		git:%{url}.git
Source:		%{url}/archive/%{git_commit}/%{realname}-%{version}.tar.gz
BuildRequires:	erlang-neotoma
BuildSystem:	rebar3

%description
A Rebar3 neotoma (Parser Expression Grammar) compiler.

%files
%license LICENSE
%doc README.md
%{erlang_appdir}

%changelog
%autochangelog
