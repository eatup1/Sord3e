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

# ---- 主程序共享库 ----
add_library(main SHARED ${SWD3E_SOURCES})

target_compile_features(main PRIVATE cxx_std_20)

# ---- 头文件搜索路径（让 IDE / CodeAssist 不红、可补全）----
target_include_directories(main PRIVATE
    "${OPENSWD3E_ROOT}/src"
    "${SWD3E_ROOT}/third_party/tomlplusplus")   # toml.hpp：工程内固定，外部根也回退到这里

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

# 阶段一：暂不接 FFmpeg（不播片）。阶段二：补 FFmpeg n9.0 ARM 静态库后解开下一行。
# target_link_libraries(main PRIVATE avformat avcodec swscale swresample avutil)
