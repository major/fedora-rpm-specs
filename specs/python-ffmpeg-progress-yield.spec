Name:           python-ffmpeg-progress-yield
Version:        1.1.4
Release:        %autorelease
Summary:        Run an ffmpeg command with progress

License:        MIT
URL:            https://github.com/slhck/ffmpeg-progress-yield
Source0:        %{url}/archive/refs/tags/v%{version}/ffmpeg-progress-yield-%{version}.tar.gz
# ffmpeg -f lavfi -i testsrc=duration=10:size=320x240:rate=25 -c:v libvpx-vp9 -crf 40 -b:v 0 -pix_fmt yuv420p tests/test.mp4
Source1:        ffmpeg-progress-yield-test.mp4
# use free encoder for tests
Patch:          %{name}-free.patch

BuildArch:      noarch

BuildRequires:  python3-devel
# Nedded for tests
BuildRequires:  /usr/bin/ffmpeg
BuildRequires:  procps-ng
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-asyncio)

%description
Run an ffmpeg command with its progress yielded.

%package -n     python3-ffmpeg-progress-yield
Summary:        %{summary}
Recommends:     %{_bindir}/ffmpeg

%description -n python3-ffmpeg-progress-yield
Run an ffmpeg command with its progress yielded.

%prep
%autosetup -p1 -n ffmpeg-progress-yield-%{version}
rm tests/test.mp4
cp -p %{S:1} tests/test.mp4

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l ffmpeg_progress_yield

%check
%{pytest} tests/test_ffmpeg_progress.py

%files -n python3-ffmpeg-progress-yield -f %{pyproject_files}
%license LICENSE.md
%doc README.md
%{_bindir}/ffmpeg-progress-yield

%changelog
%autochangelog

