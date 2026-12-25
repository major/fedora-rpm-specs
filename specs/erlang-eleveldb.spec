%global realname eleveldb

Name:		erlang-%{realname}
Version:	3.0.12
Epoch:		1
Release:	%autorelease
Summary:	Erlang LevelDB API
License:	Apache-2.0
URL:		https://github.com/basho/%{realname}
VCS:		scm:git:%{url}.git
Source0:	%{url}/archive/riak_kv-%{version}/%{realname}-%{version}.tar.gz
Source1:	https://github.com/basho/leveldb/archive/2.0.38/basho-leveldb-2.0.38.tar.gz
# Fedora/EPEL-specific
Patch1:		erlang-eleveldb-0001-Use-system-wide-snappy.patch
Patch101:	basho-leveldb-0001-Fix-least-byte-extraction.patch
BuildRequires:	erlang-cuttlefish
BuildRequires:	erlang-erl_interface
BuildRequires:	erlang-os_mon
BuildRequires:	erlang-rebar3-eqc
BuildRequires:	erlang-rebar3-pc
BuildRequires:	gcc
BuildRequires:	gcc-c++
#BuildRequires:	leveldb-devel
BuildRequires:	make
# Requires for using ps utility in tests
BuildRequires:	procps-ng
BuildRequires:	snappy-devel
BuildSystem:	rebar3

%description
Erlang LevelDB API.

%prep
%setup -q -n %{realname}-riak_kv-%{version}
rm -f c_src/build_deps.sh
rm -f c_src/snappy-1.0.4.tar.gz
%patch -P1 -p1 -b .use_systemwide
tar xvf %{SOURCE1}
cd leveldb-2.0.38
%patch -P101 -p1 -b .fix_extraction
cd -

%build -p
# Building Basho's leveldb fork first
cd leveldb-2.0.38
OPT="%{optflags}" make
cd -

%install -a
install -p -m 0644 priv/eleveldb.schema %{buildroot}%{erlang_appdir}/priv
install -p -m 0644 priv/eleveldb_multi.schema %{buildroot}%{erlang_appdir}/priv

%files
%doc README.md
%{erlang_appdir}/

%changelog
%autochangelog
