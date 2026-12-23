%bcond debug 1
%bcond check 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name ameba

Name:           crystal-%{shard_name}
Version:        1.7.1
Release:        %autorelease
Summary:        Static code analysis tool and linter for Crystal

License:        MIT
URL:            https://github.com/crystal-ameba/ameba
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches}

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.19.0
# Required by compile-time `shards version` macro in src/ameba/version.cr
BuildRequires:  shards

%global _description %{expand:
Ameba is a static code analysis tool for the Crystal programming language.
It enforces style guidelines, catches common errors, and suggests improvements.
}

%description %{_description}

%package -n %{shard_name}
Summary:        %{summary}
Provides:       %{name} = %{version}-%{release}

%description -n %{shard_name} %{_description}

%prep
%crystal_setup -n %{shard_name}-%{version}

%build
mkdir -p bin
%crystal_build -o bin/%{shard_name} src/cli.cr

%install
%crystal_install -b bin/%{shard_name}

%check
%if %{with check}
%crystal_check
%endif

%files -n %{shard_name}
%license LICENSE
%doc README.md
%{_bindir}/%{shard_name}

%changelog
%autochangelog
