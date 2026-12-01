// 阶段一 stub：本阶段不播片、不解压压缩音，FFmpeg 的解码/封装函数不会被真正调用。
// 链接期用 --unresolved-symbols=ignore-all 放过了这些未定义符号，但 Android 的 dlopen
// 在加载 libmain.so 时仍要求符号存在，否则报 "cannot locate symbol"。
// 这里为两个 FFmpeg 实现单元用到的全部第三方函数提供空定义：返回 0 / nullptr。
// 运行期只要不进入 Open/Decode 路径就不会被调到。
extern "C"
{

// libavformat / libavutil / libavcodec
void* av_malloc(...) { return 0; }
void* avio_alloc_context(...) { return 0; }
void* avformat_alloc_context(...) { return 0; }
void* av_packet_alloc(...) { return 0; }
void* av_frame_alloc(...) { return 0; }
int avcodec_receive_frame(...) { return -1; }
int avformat_open_input(...) { return -1; }
int avformat_find_stream_info(...) { return -1; }
int av_find_best_stream(...) { return -1; }
void* avcodec_alloc_context3(...) { return 0; }
int avcodec_parameters_to_context(...) { return -1; }
int avcodec_open2(...) { return -1; }
void* avcodec_find_decoder(...) { return 0; }
void avcodec_free_context(...) { }
int avformat_close_input(...) { return -1; }
int av_read_frame(...) { return -1; }
int avcodec_send_packet(...) { return -1; }
void av_packet_unref(...) { }
void av_frame_free(...) { }
void av_packet_free(...) { }
void av_frame_unref(...) { }
void av_freep(...) { }
void avio_context_free(...) { }
void av_channel_layout_default(...) { }

// libswresample
int swr_alloc_set_opts2(...) { return -1; }
int swr_init(...) { return -1; }
void swr_free(...) { }
int swr_get_out_samples(...) { return 0; }
int swr_convert(...) { return 0; }

// libswscale
void* sws_getCachedContext(...) { return 0; }
int sws_scale(...) { return 0; }
void sws_freeContext(...) { }

}  // extern "C"
