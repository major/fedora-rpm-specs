%global realname ct_helper
%global git_commit ffe567e65b7b3fc7e25a1be0d109170ed06167fa
%global git_date 20261009

Name:		erlang-%{realname}
Version:	0
Release:	%autorelease -p -s %{git_date}git%{sub %git_commit 0 7}
BuildArch:	noarch
Summary:	Helper modules for common_test suites
License:	ISC
URL:		https://github.com/ninenines/%{realname}
VCS:		git:%{url}.git
Source:		%{url}/archive/%{git_commit}/%{realname}-%{git_commit}.tar.gz
BuildSystem:	rebar3

%description
%{summary}.

%files
%license LICENSE
%doc README.md
%{erlang_appdir}/

%changelog
%autochangelog
