Name:           python-git-remote-s3
Version:        0.4.2
Release:        %autorelease
Summary:        Use Amazon S3 as a git remote

License:        Apache-2.0
URL:            https://github.com/awslabs/git-remote-s3/
Source:         %{pypi_source git_remote_s3}

BuildSystem:    pyproject
BuildOption(install):  -l git_remote_s3

BuildArch:      noarch
BuildRequires:  python3-devel


%global _description %{expand:
This library enables to use Amazon S3 as a git remote and
LFS server.  It provides an implementation of a git remote
helper to use S3 as a serverless Git server.  It also provide
an implementation of the git-lfs custom transfer to enable
pushing LFS managed files to the same S3 bucket used as remote.}

%description %_description

%package -n     python3-git-remote-s3
Summary:        %{summary}

%description -n python3-git-remote-s3 %_description


%files -n python3-git-remote-s3 -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/git-s3
%{_bindir}/git-lfs-s3
%{_bindir}/git-remote-s3
%{_bindir}/git-remote-s3+zip


%changelog
%autochangelog
