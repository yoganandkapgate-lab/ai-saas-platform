import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  const token = request.cookies.get("access_token")?.value || 
                request.headers.get("authorization")?.replace("Bearer ", "");
  
  const isAuthPage = request.nextUrl.pathname.startsWith("/auth");
  const isProtected = request.nextUrl.pathname !== "/" && !isAuthPage;

  // No token - redirect to auth for protected routes
  if (isProtected && !token) {
    return NextResponse.redirect(new URL("/auth", request.url));
  }

  // Has token but on auth page - redirect to bots
  if (isAuthPage && token) {
    return NextResponse.redirect(new URL("/bots", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};