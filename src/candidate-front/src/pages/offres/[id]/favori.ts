import type { APIRoute } from 'astro'
import { relay } from '../../../lib/django'

export const POST: APIRoute = ({ params, request }) => relay(request, `/offres/${Number(params.id)}/favori`)
