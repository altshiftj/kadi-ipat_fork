const glob = require('glob');
const path = require('path');

const VueLoaderPlugin = require('vue-loader/lib/plugin');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');

const scriptsDir = './scripts/';
const entry = {
  main: scriptsDir + 'main.js'
};

glob.sync(scriptsDir + 'app/**/*.js').forEach(fileName => {
  entry[fileName.substring(scriptsDir.length, fileName.length - 3)] = fileName;
});

module.exports = {
  entry: entry,
  output: {
    filename: '[name].js',
    path: path.join(__dirname, '../static/dist')
  },
  plugins: [
    new VueLoaderPlugin(),
    new MiniCssExtractPlugin({
      filename: '[name].css',
    })
  ],
  resolve: {
    alias: {
      vue: 'vue/dist/vue.common.js'
    },
    modules: ['.',  './node_modules']
  },
  performance: {
    hints: false
  },
  devtool: 'source-map',
  module: {
    rules: [
      {
        test: /\.vue$/,
        loader: 'vue-loader'
      },
      {
        test: /\.css$/,
        use: ['vue-style-loader', 'css-loader']
      },
      {
        test: /\.scss$/,
        use: ['vue-style-loader', 'css-loader', 'sass-loader']
      },
      {
        test: /\/styles\/main\.scss$/,
        use: [MiniCssExtractPlugin.loader, 'css-loader', 'sass-loader']
      },
      {
        test: /\.(woff2?|ttf|eot|svg)$/,
        use: [
          {
            loader: 'file-loader',
            options: {
              name: '[name].[ext]',
              outputPath: 'fonts/'
            }
          }
        ]
      }
    ]
  }
};
