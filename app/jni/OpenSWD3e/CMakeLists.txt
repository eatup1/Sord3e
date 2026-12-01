# OpenSWD3e 核心 → Android 的 libmain.so
# 本目录已 vendor 游戏源码（src/）与 toml++ 头文件（third_party/），
# 因此默认无需任何环境变量即可被 Android Studio / CodeAssist 索引与配置。
#
# SDL3 在 Android 上经 SDL_main 宏接管 C++ main()，无需写 JNI；
# Android 要求主程序编成名为 main 的共享库（libmain.so）。

cmake_minimum_required(VERSION 3.16)

set(SWD3E_ROOT ${CMAKE_CURRENT_SOURCE_DIR})

# ---- 收集源文件 ----
# 默认编译工程内 vendor 的 src/；如想改用外部拷贝，可传 -DOPENSWD3E_ROOT=<外部根> 覆盖。
if(NOT DEFINED OPENSWD3E_ROOT)
    set(OPENSWD3E_ROOT ${SWD3E_ROOT})
endif()

file(GLOB_RECURSE SWD3E_SOURCES CONFIGURE_DEPENDS
    "${OPENSWD3E_ROOT}/src/*.cpp"
    "${OPENSWD3E_ROOT}/src/*.c")
# DirectX / Win32 专有的桌面实现，Android 不编入
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "_win\\.c(pp)?$")
# 单元测试目录（若外部根带有）
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "/tests/")
# audio_decoder.cpp / media_decoder.cpp 保留在编译列表：它们的 FFmpeg 头由 CI 提供，
# FFmpeg 第三方函数不在 arm64 链接（见末尾链接选项忽略），阶段一不播片/不解压压缩音。

# ---- 生成 build_options.h（上游用 configure_file；仓库只提供 .in 模板）----
set(SWD3_DIAGNOSTICS false)
configure_file(
    "${OPENSWD3E_ROOT}/src/core/build_options.h.in"
    "${CMAKE_CURRENT_BINARY_DIR}/generated/core/build_options.h"
    @ONLY)

# ---- 主程序共享库 ----
add_library(main SHARED ${SWD3E_SOURCES})

target_compile_features(main PRIVATE cxx_std_20)

# 禁用 toml++ 异常：TOML_EXCEPTIONS=0 时 toml::parse 返回 parse_result（带 error()/table()）
target_compile_definitions(main PRIVATE TOML_EXCEPTIONS=0)

# ---- 头文件搜索路径（让 IDE / CodeAssist 不红、可补全）----
target_include_directories(main PRIVATE
    "${OPENSWD3E_ROOT}/src"
    "${CMAKE_CURRENT_BINARY_DIR}/generated"
    "${SWD3E_ROOT}/third_party/tomlplusplus")   # toml.hpp：工程内固定，外部根也回退到这里

# CI apt 装的 FFmpeg 开发头：NDK --sysroot 不搜 host /usr/include。
# 优先读取 build.yml 自动探测写入的 FFMPEG_INC 环境变量；兜底加候选 multiarch 目录。
if(DEFINED ENV{FFMPEG_INC})
    target_include_directories(main PRIVATE "$ENV{FFMPEG_INC}")
endif()
target_include_directories(main PRIVATE
    /usr/include/x86_64-linux-gnu
    /usr/local/include)

# ARM 无 SSE2：去掉上游 -msse2/-mfpmath=sse，只保留浮点无收缩与严格别名
target_compile_options(main PRIVATE -ffp-contract=off -fno-strict-aliasing)

# ---- SDL3 链接（SDL3 target 由顶层 jni/CMakeLists.txt 提供）----
if(TARGET SDL3::SDL3-static)
    # 优先静态 SDL，避免运行时再找 libSDL3.so
    target_link_libraries(main PRIVATE SDL3::SDL3-static)
elseif(TARGET SDL3::SDL3)
    target_link_libraries(main PRIVATE SDL3::SDL3)
else()
    message(FATAL_ERROR
        "SDL3 target 未提供。请确认 SDL3 源码已 clone 到 app/jni/SDL 并被顶层 add_subdirectory。")
endif()

# ---- Android 系统库 ----
target_link_libraries(main PRIVATE log android m)

# 阶段一不链 FFmpeg：忽略 arm64 上找不到的 FFmpeg 第三方函数符号（运行期不走到解码/播片）
target_link_options(main PRIVATE "-Wl,--unresolved-symbols=ignore-all")
