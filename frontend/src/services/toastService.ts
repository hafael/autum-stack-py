type ToastType = 'success' | 'error' | 'info'

class ToastService {
  private static instance: ToastService
  private addToastFn: ((message: string, type: ToastType) => void) | null = null

  private constructor() {}

  public static getInstance(): ToastService {
    if (!ToastService.instance) {
      ToastService.instance = new ToastService()
    }
    return ToastService.instance
  }

  public register(fn: (message: string, type: ToastType) => void) {
    this.addToastFn = fn
  }

  public success(message: string) {
    this.addToastFn?.(message, 'success')
  }

  public error(message: string) {
    this.addToastFn?.(message, 'error')
  }

  public info(message: string) {
    this.addToastFn?.(message, 'info')
  }
}

export default ToastService.getInstance()
