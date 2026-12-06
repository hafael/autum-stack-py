import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { logger } from '../services/logger'

describe('frontend logger service', () => {
  const originalFetch = globalThis.fetch

  beforeEach(() => {
    globalThis.fetch = vi.fn().mockResolvedValue(new Response(JSON.stringify({ status: 'accepted' }), { status: 202 }))
  })

  afterEach(() => {
    globalThis.fetch = originalFetch
    vi.restoreAllMocks()
  })

  it('sends log entries with explicit levels to /logs/frontend', () => {
    const infoSpy = vi.spyOn(console, 'info').mockImplementation(() => {})
    const warnSpy = vi.spyOn(console, 'warn').mockImplementation(() => {})
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})

    logger.info('User opened dashboard', { tab: 'overview' })
    logger.warning('Slow response', { latencyMs: 1200 })
    logger.error('Failed to save profile', { code: 500 })
    logger.critical('Fatal bootstrap failure')

    expect(infoSpy).toHaveBeenCalledTimes(1)
    expect(warnSpy).toHaveBeenCalledTimes(1)
    expect(errorSpy).toHaveBeenCalledTimes(2)

    const fetchMock = globalThis.fetch as ReturnType<typeof vi.fn>
    expect(fetchMock).toHaveBeenCalledTimes(4)

    const firstBody = JSON.parse(fetchMock.mock.calls[0][1].body)
    expect(firstBody.level).toBe('INFO')
    expect(firstBody.message).toBe('User opened dashboard')
    expect(firstBody.context).toEqual({ tab: 'overview' })

    const fourthBody = JSON.parse(fetchMock.mock.calls[3][1].body)
    expect(fourthBody.level).toBe('CRITICAL')
  })

  it('does not throw when backend log transport fails', () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new Error('Network down'))
    vi.spyOn(console, 'error').mockImplementation(() => {})

    expect(() => logger.error('Offline error')).not.toThrow()
  })
})
