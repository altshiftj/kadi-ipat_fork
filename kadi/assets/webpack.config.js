const glob = require('glob');
const path = require('path');

const VueLoaderPlugin = require('vue-loader/lib/plugin');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');

const entry = {
  main: './scripts/main.js'
};

glob.sync('./scripts/app/**/*.js').forEach(fileName => {
  entry[fileName.substring(10, fileName.length - 3)] = fileName;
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
      filename: 'main.css',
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
        test: /\.scss$/,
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
