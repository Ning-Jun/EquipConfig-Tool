import axios from 'axios';
import { ElMessage } from 'element-plus';

/**
 * 统一请求封装：
 * - 后端返回纯 JSON（无统一包装结构），响应体直接作为 Promise 结果返回
 * - 出错时抛出的 Error 携带 status / body，便于调用方细分处理（如模板占用 409）
 */
const request = axios.create({
  baseURL: '',
  timeout: 30000,
});

request.interceptors.response.use(
  (res) => res.data,
  (error) => {
    const status = error?.response?.status;
    const body = error?.response?.data;
    let message = '请求失败';
    if (body) {
      const detail = body.detail ?? body.message ?? body.error;
      if (typeof detail === 'string') {
        message = detail;
      } else if (detail?.message) {
        message = detail.message;
      }
    }
    if (!status || status >= 500) {
      ElMessage({ message, type: 'error' });
    }
    const err = new Error(message);
    err.status = status;
    err.body = body;
    return Promise.reject(err);
  }
);

export default request;
