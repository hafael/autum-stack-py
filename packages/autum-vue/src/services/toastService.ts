export type ToastType = 'success' | 'error' | 'info'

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

  public register(fn: (message: string, type: ToastType) => void): void {
    this.addToastFn = fn
  }

  public success(message: string): void {
    this.addToastFn?.(message, 'success')
  }

  public error(message: string): void {
    this.addToastFn?.(message, 'error')
  }

  public info(message: string): void {
    this.addToastFn?.(message, 'info')
  }
}

export const toastService = ToastService.getInstance()
export default toastService
