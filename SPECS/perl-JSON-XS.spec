Name:           perl-JSON-XS
Epoch:          1
Version:        4.04
Release:        1%{?dist}
Summary:        Fast and correct JSON serialization for Perl
Summary(ru):    Быстрая и корректная сериализация JSON для Perl
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/JSON-XS
Source0:        https://cpan.metacpan.org/modules/by-module/JSON/JSON-XS-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: Исключаем лишние Provides/Requires для perl shared objects.
# EN: Filter out unnecessary Provides/Requires for perl shared objects.
%{?perl_default_filter}

# RU: Инструменты Perl для сборки XS-модуля.
# EN: Perl toolchain for building an XS module.
BuildRequires:  perl
BuildRequires:  perl-devel
BuildRequires:  perl(Canary::Stability)
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76

# RU: Зависимости модуля (сборка/выполнение).
# EN: Module dependencies (build/runtime).
BuildRequires:  perl(common::sense)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(Types::Serialiser)
BuildRequires:  perl(XSLoader)

# RU: Зависимости для поставляемого CLI-скрипта.
# EN: Dependencies for the shipped CLI script.
BuildRequires:  perl(Getopt::Long)
BuildRequires:  perl(Storable)
BuildRequires:  perl(strict)

# RU: Тестовый набор.
# EN: Test suite.
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(Encode)
BuildRequires:  perl(Test)
BuildRequires:  perl(Test::Harness)
BuildRequires:  perl(Test::More)
BuildRequires:  perl(Tie::Array)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(utf8)
BuildRequires:  perl(warnings)

%description
JSON::XS converts Perl data structures to JSON and back. Its primary goal is
correctness and its secondary goal is speed, achieved by implementing critical
parts in C.

%description -l ru
JSON::XS — XS-реализация сериализации и десериализации JSON для Perl. Основная
цель модуля — строгая корректность обработки JSON, вторичная — максимальная
производительность. Для достижения высокой скорости критические части
реализованы на C.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl(Test::Harness)

%description -n %{name}-tests
Tests shipped with %{name}. Execute them with:
"%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Набор тестов из %{name}. Запуск:
"%{_libexecdir}/%{name}/test".

%prep
%autosetup -n JSON-XS-%{version}

# RU: Убираем CRLF из тестов (иногда встречается в апстриме).
# EN: Strip CRLF from tests (sometimes present in upstream).
sed -i 's/\r//' t/*

# RU: Исправляем нестандартные shebang в примерах и убираем executable-bit.
# EN: Fix non-standard shebangs in examples and drop executable bit.
%{__perl} -MConfig -pi -e 's|^#!/opt/bin/perl|$Config{startperl}|' eg/*
chmod -x eg/*

# RU: Приводим perl-тесты к корректному shebang и делаем их исполняемыми.
# EN: Fix perl test shebangs and make them executable.
for F in t/*.t; do
    %{__perl} -i -MConfig -ple \
        'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl}{$Config{startperl}}' "$F"
    chmod 0755 "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    OPTIMIZE="%{optflags}" \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1 \
    </dev/null

%make_build

%install
%make_install

%perl_process_packlist
%perl_gen_filelist

# RU: Устанавливаем тесты в libexec для опционального запуска после установки.
# EN: Install tests into libexec for optional execution post-install.
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}/t

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} || exit 1
exec prove -I . -j "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)" t
EOF
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/test

# RU: Корректируем права доступа.
# EN: Normalize permissions.
%{_fixperms} %{buildroot}

%check
%make_build test

%files -f %{name}.files
%license COPYING
%doc Changes README eg/
%{_bindir}/json_xs

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Fri Jan 16 2026 NiceOS Team <niceos@ncsgp.ru> - 4.04-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
