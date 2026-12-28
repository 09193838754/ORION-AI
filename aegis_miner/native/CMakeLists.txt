cmake_minimum_required(VERSION 3.16)
project(aegis_sha256d_worker LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(OpenSSL REQUIRED COMPONENTS Crypto)
find_package(Threads REQUIRED)

add_executable(aegis_sha256d_worker sha256d_worker.cpp)
target_link_libraries(aegis_sha256d_worker PRIVATE OpenSSL::Crypto Threads::Threads)
if(MSVC)
  target_compile_options(aegis_sha256d_worker PRIVATE /O2)
else()
  target_compile_options(aegis_sha256d_worker PRIVATE -O3)
endif()
