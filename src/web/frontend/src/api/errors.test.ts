import { describe, expect, it } from 'vitest'
import { UNEXPECTED_ERROR_TEXT } from '@/constants/errors'
import { errorText, hasErrorCode, HttpError, parseFieldErrors } from './errors'

const invalidSiret = {
  code: 'invalid',
  message: 'Les données envoyées ne sont pas valides.',
  fields: { siret: ['SIRET invalide.'] },
}

describe('httpError', () => {
  it('exposes the code and the field errors of the ATS format', () => {
    const error = new HttpError(400, 'Bad Request', invalidSiret)

    expect(error.code).toBe('invalid')
    expect(error.fields).toEqual({ siret: ['SIRET invalide.'] })
    expect(hasErrorCode(error, 'invalid')).toBe(true)
  })

  it('has no code for a body in a former format', () => {
    const error = new HttpError(403, 'Forbidden', { error: 'Forbidden.' })

    expect(error.code).toBeUndefined()
    expect(error.fields).toEqual({})
  })
})

describe('errorText', () => {
  it('falls back to the unexpected error text for a code missing from the catalogue', () => {
    const error = new HttpError(400, 'Bad Request', { code: 'code_from_a_newer_back', message: 'Nouveau.' })

    expect(errorText(error)).toBe(UNEXPECTED_ERROR_TEXT)
  })
})

describe('parseFieldErrors', () => {
  it('reads the field errors under fields in the ATS format', () => {
    expect(parseFieldErrors(invalidSiret)).toEqual({ siret: ['SIRET invalide.'] })
  })

  it('returns {} for invalid inputs and skips DRF meta keys', () => {
    expect(parseFieldErrors(null)).toEqual({})
    expect(parseFieldErrors(undefined)).toEqual({})
    expect(parseFieldErrors('error')).toEqual({})
    expect(parseFieldErrors([1, 2])).toEqual({})
    expect(parseFieldErrors({
      detail: 'global',
      message: 'ignored',
      status: 'error',
      type: 'X',
      email: ['Invalid'],
    })).toEqual({ email: ['Invalid'] })
  })

  it('parses string field values', () => {
    expect(parseFieldErrors({ email: 'Invalid email' })).toEqual({
      email: ['Invalid email'],
    })
  })

  it('reads errors from custom handler details payload', () => {
    expect(parseFieldErrors({
      status: 'error',
      details: {
        email: ['Invalid'],
        name: 'Required',
      },
    })).toEqual({ email: ['Invalid'], name: ['Required'] })
  })
})
