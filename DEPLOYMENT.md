# UI Design Studio - Deployment Guide

## 🚀 Quick Deploy to Vercel

This project is designed for instant deployment on Vercel with minimal setup.

### Prerequisites
- GitHub account
- Vercel account
- Cerebras API key (optional for demo)

### Step 1: Fork and Clone
```bash
git clone https://github.com/yourusername/ui-design-studio.git
cd ui-design-studio
```

### Step 2: Deploy Backend
1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "New Project"
3. Import the `backend` folder
4. Set environment variables:
   - `SECRET_KEY`: Generate a secure random string
   - `CEREBRAS_API_KEY`: Your Cerebras API key (optional)
5. Deploy

### Step 3: Deploy Frontend
1. In Vercel Dashboard, create another project
2. Import the `client` folder
3. Set environment variables:
   - `VITE_API_URL`: Your backend URL (e.g., `https://your-backend.vercel.app`)
4. Deploy

### Step 4: Update API URL
1. Copy your backend URL from Vercel
2. Update `client/vercel.json` with the correct API URL
3. Redeploy the frontend

## 🐳 Docker Deployment

### Local Development
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production
```bash
# Build and start
docker-compose -f docker-compose.prod.yml up -d
```

## 🔧 Environment Variables

### Backend (.env)
```env
SECRET_KEY=your-super-secret-key-change-in-production
CEREBRAS_API_KEY=your_cerebras_api_key_here
DATABASE_URL=postgresql://user:password@localhost:5432/ui_studio
REDIS_URL=redis://localhost:6379
```

### Frontend (.env.local)
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## 📱 Mobile Support

The application is fully responsive and works on:
- Desktop (Chrome, Firefox, Safari, Edge)
- Mobile (iOS Safari, Android Chrome)
- Tablet (iPad, Android tablets)

## 🔒 Security Features

- JWT-based authentication
- CORS protection
- Input validation
- Rate limiting
- Secure headers
- XSS protection

## 📊 Monitoring

The application includes:
- Health check endpoints
- Real-time status monitoring
- Error tracking
- Performance metrics

## 🚀 Performance

- Optimized bundle sizes
- Lazy loading
- Image optimization
- CDN ready
- Caching strategies

## 🛠️ Troubleshooting

### Common Issues

1. **CORS Errors**
   - Ensure backend CORS is configured for your frontend domain
   - Check environment variables

2. **WebSocket Connection Issues**
   - Verify WebSocket URL in frontend
   - Check if backend supports WebSockets

3. **Authentication Issues**
   - Clear localStorage and try again
   - Check token expiration

4. **Build Errors**
   - Ensure all dependencies are installed
   - Check Node.js and Python versions

### Support

For issues and questions:
- Check the logs in Vercel dashboard
- Review the API documentation
- Open an issue on GitHub

## 🎯 Production Checklist

- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Domain configured
- [ ] Monitoring set up
- [ ] Error tracking enabled
- [ ] Performance monitoring active
- [ ] Security headers configured
- [ ] Rate limiting enabled
- [ ] Database backups scheduled
- [ ] CDN configured (optional)

## 📈 Scaling

The application is designed to scale:
- Stateless backend design
- Database connection pooling
- Redis caching
- CDN integration
- Load balancing ready

## 🔄 Updates

To update the application:
1. Pull latest changes
2. Update environment variables if needed
3. Redeploy on Vercel
4. Test functionality

## 📞 Support

For deployment support:
- GitHub Issues
- Vercel Documentation
- Project README
