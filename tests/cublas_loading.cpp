// Does cuBLAS start reliably with all GPU code loaded at start (EAGER), or only with loading on first use (LAZY)?
// It opens cuBLAS twice and runs three small bf16 products, like an engine that reads prompts does. Exit code 0 means fine.
//
//   /usr/local/cuda-13.2/bin/nvcc -o cublas_loading cublas_loading.cpp -lcublas
//   for m in LAZY EAGER; do bad=0; for i in $(seq 12); do CUDA_MODULE_LOADING=$m ./cublas_loading >/dev/null || bad=$((bad+1)); done; echo "$m: $bad bad of 12"; done
//
// On our RTX 5090 Laptop GPU with cuBLAS 13.4.1 and driver 595.58.03: LAZY 0 bad of 24, EAGER 11 bad of 24.
#include <cublas_v2.h>
#include <cuda_runtime.h>
#include <cstdio>

static int fail(const char* what, int status) { printf("FAILED %s, status %d\n", what, status); return 1; }

int main() {
  const int K = 5120, M = 2048, N = 512;
  const size_t work = 32u << 20;
  cudaStream_t stream;
  cublasHandle_t h[2];
  if (int e = cudaStreamCreateWithFlags(&stream, cudaStreamNonBlocking)) return fail("stream", e);
  for (auto& x : h) if (int e = cublasCreate(&x)) return fail("cublasCreate", e);

  void *a, *b, *w;
  float *y, *one, *zero, f = 1;
  if (cudaMalloc(&a, size_t(K) * M * 2) || cudaMalloc(&b, size_t(K) * N * 2) || cudaMalloc((void**)&y, size_t(M) * N * 4) ||
      cudaMalloc(&w, work) || cudaMalloc((void**)&one, 4) || cudaMalloc((void**)&zero, 4)) return fail("memory", 1);
  cudaMemset(a, 0, size_t(K) * M * 2);
  cudaMemset(b, 0, size_t(K) * N * 2);
  cudaMemset(zero, 0, 4);
  cudaMemcpy(one, &f, 4, cudaMemcpyHostToDevice);

  cublasSetPointerMode(h[0], CUBLAS_POINTER_MODE_DEVICE);
  cublasSetStream(h[0], stream);
  cublasSetWorkspace(h[0], w, work);
  for (int n : {N, 101, 7})
    if (int e = cublasGemmEx(h[0], CUBLAS_OP_T, CUBLAS_OP_N, M, n, K, one, a, CUDA_R_16BF, K, b, CUDA_R_16BF, K, zero, y, CUDA_R_32F, M,
                             CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT)) return fail("product", e);
  if (int e = cudaStreamSynchronize(stream)) return fail("finish", e);
  puts("OK");
  return 0;
}
