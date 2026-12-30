Name:           python-drain3-improved
Version:        0.10.0
Release:        %autorelease
Summary:        Persistent and streaming log template miner

# drain3/simple_profiler.py is Apache-2.0
%global upstream_license MIT
License:        %{upstream_license} AND Apache-2.0
URL:            https://github.com/jpodivin/Drain3-improved
Source:         %{url}/archive/v%{version}/Drain3-improved-%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(install):  -l drain3
BuildOption(generate_buildrequires): -x kafka,redis,valkey

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest


%global _description %{expand:
Drain3 is an online log template miner that can extract templates (clusters)
from a stream of log messages in a timely manner. It employs a parse tree with
fixed depth to guide the log group search process, which effectively avoids
constructing a very deep and unbalanced tree.
}

%description %_description

%package -n     python3-drain3-improved
Summary:        %{summary}
# This package is a fork, and uses same namespace, but
# it should not replace the old one.
Conflicts:      python3-drain3

%description -n python3-drain3-improved %_description

%pyproject_extras_subpkg -n python3-drain3-improved kafka,redis,valkey


%prep -a
# Fedora has older version, and they are just fine
%pyproject_patch_dependency redis:drop_lower
%pyproject_patch_dependency kafka-python:drop_lower

%check -a
%pytest

%files -n python3-drain3-improved -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
