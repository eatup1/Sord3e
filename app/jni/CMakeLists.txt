# 顶层 CMake：SDL3 提供方式 + OpenSWD3e 核心
cmake_minimum_required(VERSION 3.16)

project(GAME C CXX)

# ---- SDL3 提供方式 ----
# 方式 A（推荐）：把 SDL3 release-3.4.18 源码放到 jni/SDL（setup_and_build.sh 会自动 clone）。
# 方式 B：安装 SDL3 Android 预编译包，由 find_package 找到。
# 这里先检测方式 A。
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/SDL/CMakeLists.txt)
    # 静态 SDL，避免额外 .so 依赖；关掉 SDL 自带测试 / 示例
    set(SDL_STATIC ON CACHE BOOL "" FORCE)
    set(SDL_SHARED OFF CACHE BOOL "" FORCE)
    set(SDL_TEST_LIBRARY OFF CACHE BOOL "" FORCE)
    set(SDL_TESTS OFF CACHE BOOL "" FORCE)
    set(SDL_EXAMPLES OFF CACHE BOOL "" FORCE)
    add_subdirectory(SDL)
else()
    # fail-fast：SDL3 缺失时直接报错，避免静默打出不含 main.so 的空 APK
    message(FATAL_ERROR
        "SDL3 源码未找到：${CMAKE_CURRENT_SOURCE_DIR}/SDL/CMakeLists.txt\n"
        "SDL3 release-3.4.18 应随本包内置在 app/jni/SDL；若被误删，重新解压完整包，\n"
        "或手动 clone：git clone --depth 1 --branch release-3.4.18 https://github.com/libsdl-org/SDL.git app/jni/SDL")
endif()

# ---- OpenSWD3e 核心（已 vendor 在本目录下）----
add_subdirectory(OpenSWD3e)
