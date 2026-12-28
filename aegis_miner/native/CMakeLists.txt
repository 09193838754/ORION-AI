cmake_minimum_required(VERSION 3.16)
project(aegis_sha256d_worker LANGUAGES CXX)

enable_testing()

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


# RandomX is an optional CPU-oriented proof-of-work backend. The SHA-256d
# reference worker remains buildable when RandomX development files are absent.
find_path(RANDOMX_INCLUDE_DIR randomx.h)
find_library(RANDOMX_LIBRARY NAMES randomx)
if(RANDOMX_INCLUDE_DIR AND RANDOMX_LIBRARY)
  add_executable(aegis_randomx_worker randomx_worker.cpp)
  target_include_directories(aegis_randomx_worker PRIVATE ${RANDOMX_INCLUDE_DIR})
  target_link_libraries(aegis_randomx_worker PRIVATE ${RANDOMX_LIBRARY} Threads::Threads)
  if(MSVC)
    target_compile_options(aegis_randomx_worker PRIVATE /O2)
  else()
    target_compile_options(aegis_randomx_worker PRIVATE -O3)
  endif()
  message(STATUS "AEGIS RandomX CPU backend enabled")

  # Known-answer test against the upstream RandomX C API. This is a local
  # correctness test only; it does not connect to a pool or mine for payout.
  add_executable(aegis_randomx_vector_test ../../tests/native/test_randomx_vectors.cpp)
  target_include_directories(aegis_randomx_vector_test PRIVATE ${RANDOMX_INCLUDE_DIR})
  target_link_libraries(aegis_randomx_vector_test PRIVATE ${RANDOMX_LIBRARY} Threads::Threads)
  add_test(NAME aegis_randomx_vector_test COMMAND aegis_randomx_vector_test)
else()
  message(STATUS "RandomX development library not found; skipping optional CPU backend and vector test")
endif()


# Pure C++ tests for pool-target conversion/comparison; no RandomX dependency.
add_executable(aegis_pow_target_test ../../tests/native/test_pow_target.cpp)
target_include_directories(aegis_pow_target_test PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_options(aegis_pow_target_test PRIVATE -Wall -Wextra -Werror)
add_test(NAME aegis_pow_target_test COMMAND aegis_pow_target_test)
